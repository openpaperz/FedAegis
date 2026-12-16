x = 10:10:200;
my = [1.93, 1.68, 1.61, 1.52, 1.47, 1.42, 1.45, 1.45, 1.40, 1.38, 1.34, 1.71, 1.46, 1.40, 1.38, 1.46, 1.64, 1.47, 1.42, 1.46];
krum = [1.95, 1.70, 1.70, 1.57, 1.47, 1.60, 1.77, 2.27, 2.16, 1.87, 1.85, 2.10, 1.97, 2.67, 2.27, 2.93, 2.70, 2.23, 2.53, 3.18];
user = [2.06, 2.00, 1.94, 1.87, 1.83, 1.84, 1.82, 1.88, 2.11, 2.51, 2.35, 3.12, 3.27, 4.24, 4.61, 4.83, 5.66, 6.61, 6.50, 6.23];
avg = [2.07, 2.01, 1.95, 1.89, 1.86, 1.85, 1.83, 1.85, 2.00, 2.43, 2.37, 3.27, 3.60, 4.67, 5.09, 5.42, 6.17, 7.04, 6.98, 6.78];

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([1.0, 7.5]); % Set the axis limits.
yticks(1.0:1:7); % Set the tick positions.


fig = gcf;
fig.Position(4) = fig.Position(4) * 0.98;
%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/cifar10_backdoor_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
