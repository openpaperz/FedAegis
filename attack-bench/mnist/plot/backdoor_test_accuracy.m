x = 10:10:200;
my = [64.61, 72.0, 75.31, 77.43, 79.02, 80.38, 80.81, 81.77, 82.1, 81.99, 82.36, 82.67, 82.45, 82.54, 82.84, 83.34, 83.96, 84.24, 84.47, 84.7];
my=my/100;
krum = [4.14, 9.532, 24.81, 23.07, 25.8, 24.65, 25.71, 22.43, 23.01, 20.53, 20.18, 17.64, 18.62, 16.47, 15.14, 16.0, 14.82, 13.51, 13.23, 12.34];
krum = krum /100;

user = [2.403, 5.369, 13.21, 11.31, 12.17, 12.86, 12.96, 12.62, 11.39, 10.29, 9.351, 9.227, 9.239, 8.641, 8.55, 8.359, 8.731, 8.032, 7.716, 7.592];
user = user/100;

avg = [2.719, 7.332, 18.08, 17.96, 20.06, 21.36, 22.09, 22.15, 21.78, 20.0, 19.3, 18.21, 18.36, 17.45, 16.82, 16.33, 17.01, 15.78, 15.67, 15.21];
avg = avg/100;

dp = [6.407, 6.791, 23.5, 32.83, 31.99, 31.33, 37.12, 34.57, 35.65, 34.6, 24.59, 37.74, 36.98, 28.75, 23.68, 36.49, 26.55, 27.2, 31.58, 25.84];
dp = dp/100;

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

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
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

lgd = legend('FontWeight', 'bold');
lgd.Position = [0.65, 0.56, 0.2, 0.25];

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.0, 0.885]); % Set the Y-axis limits.
yticks(0.0:0.1:0.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_backdoor_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
